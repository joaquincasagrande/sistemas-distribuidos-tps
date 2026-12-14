import {Entity, model, property} from '@loopback/repository';

@model()
export class Carrito extends Entity {
  @property({
    type: 'string',
    id: true,
    generated: true,
  })
  id?: string;

  @property({
    type: 'string',
    required: true,
  })
  usuarioId!: string;

  @property({
    type: 'array',
    itemType: 'string',
    default: [],
  })
  articulosIds?: string[];

  @property({
    type: 'date',
    defaultFn: 'now',
  })
  fechaCreacion?: string;

  @property({
    type: 'string',
    default: 'abierto',
  })
  estado?: string;

  constructor(data?: Partial<Carrito>) {
    super(data);
  }
}

export interface CarritoRelations {
  // describe navigational properties here
}

export type CarritoWithRelations = Carrito & CarritoRelations;
